/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parse_number.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 05:26:08 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 13:41:41 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

static int	parse_digits(const char *str, long limit, long *number)
{
	int	digit;

	*number = 0;
	while (*str)
	{
		if (*str < '0' || *str > '9')
			return (0);
		digit = *str - '0';
		if (*number > (limit - digit) / 10)
			return (0);
		*number = *number * 10 + digit;
		str++;
	}
	return (1);
}

int	ft_parse_number(const char *str, int *result)
{
	long	number;
	long	limit;
	int		sign;

	if (!str || !result || !*str)
		return (0);
	sign = 1;
	if (*str == '-' || *str == '+')
	{
		if (*str == '-')
			sign = -1;
		str++;
	}
	if (!*str)
		return (0);
	limit = INT_MAX;
	if (sign == -1)
		limit = (long)INT_MAX + 1;
	if (!parse_digits(str, limit, &number))
		return (0);
	*result = (int)(number * sign);
	return (1);
}
