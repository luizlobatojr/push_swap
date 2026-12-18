/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_stack.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:17:10 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 10:41:08 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(void)
{
	t_stack	a;

	ft_stack_init(&a);
	printf("TOP: %p\n", (void *)a.top);
	printf("SIZE: %d\n", a.size);
	return (0);
}
