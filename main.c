/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/06 18:43:52 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/06 19:31:50 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int			parse_args(int ac, char **av, t_opts *o, int **vals);

static int	fail(void)
{
	write(2, "Error\n", 6);
	return (1);
} 

int	main(int argc, char **argv)
{
	t_opts	o;
	t_ctx	c;
	int		*vals;
	int		n;

	if (argc < 2)
		return (0);
	
	n = parse_args(argc, argv, &o, &vals);
	if (n < 0)
		return (fail());
	if (n == 0)
		return (0);
	return (0);
}

int	parse_args(int ac, char **av, t_opts *o, int **vals)
{
	

}